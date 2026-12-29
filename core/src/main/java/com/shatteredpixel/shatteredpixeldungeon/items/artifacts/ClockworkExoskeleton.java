/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 (스팀펑크 5성 고유 유물)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.artifacts;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Regeneration;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.Viscosity;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfEnergy;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.plants.Swiftthistle;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;
import java.util.ArrayList;

//태엽식 강화 외골격 (스팀펑크 고유 유물, 5성 뽑기 전용)
//가동하면 충전 1칸당 3턴 동안, 영웅이 움직이고 싸워도 시간이 흐르지 않음 (적을 공격해도 풀리지 않음).
//한 번에 2칸 이상 쓰면 과열: 끝날 때 그 턴 수만큼 취약 + 턴당 최대 체력 4%의 점성 피해(나중에 나눠 받음)
public class ClockworkExoskeleton extends Artifact {

	public static final String AC_ACTIVATE = "ACTIVATE";
	public static final int TURNS_PER_CHARGE = 3;
	//평행세계의 외골격(어나더 마스터): 1칸당 2턴, 대신 과열하지 않음
	public static final int PARALLEL_TURNS = 2;

	private int perCharge(){
		return masterForged ? PARALLEL_TURNS : TURNS_PER_CHARGE;
	}

	private boolean hot( int used ){
		return !masterForged && used >= 2;
	}
	public static final float OVERHEAT_DMG_PER_TURN = 0.04f;

	{
		image = ItemSpriteSheet.CLOCKWORK_EXOSKELETON;
		levelCap = 10;
		charge = 3;
		chargeCap = 3;
		defaultAction = AC_ACTIVATE;
		bones = false;
	}

	//충전 칸: 3칸에서 강화 3마다 +1 (최대 6칸)
	private void updateCap(){
		if (charge > cap()) charge = cap();
	}

	//마스터의 변형인지는 만든 뒤에 정해지므로 물을 때마다 셈 (뽑은 직후에는 늘어난 칸이 적용되지 않았음)
	@Override
	protected int cap(){
		chargeCap = 3 + level() / 3 + (masterForged ? 1 : 0);   //마스터의 변형: +1칸
		return super.cap();
	}

	@Override
	public com.shatteredpixel.shatteredpixeldungeon.items.Item level( int value ) {
		super.level( value );
		updateCap();
		return this;
	}

	@Override
	public com.shatteredpixel.shatteredpixeldungeon.items.Item upgrade() {
		super.upgrade();
		updateCap();
		charge = Math.min( cap(), charge + 1 );
		return this;
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		if (isEquipped( hero ) && !cursed && hero.buff( MagicImmune.class ) == null && charge > 0
				&& hero.buff( Drive.class ) == null){
			actions.add( AC_ACTIVATE );
		}
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (!action.equals( AC_ACTIVATE )) return;
		if (hero.buff( MagicImmune.class ) != null) return;

		if (!isEquipped( hero )){
			GLog.i( Messages.get( Artifact.class, "need_to_equip" ) );
		} else if (hero.buff( Drive.class ) != null){
			GLog.i( Messages.get( this, "already" ) );
		} else if (charge <= 0){
			GLog.i( Messages.get( this, "no_charge" ) );
		} else if (cursed){
			GLog.i( Messages.get( this, "cursed" ) );
		} else {
			final int max = charge;
			String[] opts = new String[ max ];
			for (int i = 1; i <= max; i++){
				opts[i - 1] = Messages.get( this, hot( i ) ? "opt_hot" : "opt", i, i * perCharge() );
			}
			GameScene.show( new WndOptions( new ItemSprite( this ), Messages.titleCase( name() ),
					Messages.get( this, "prompt" ), opts ){
				@Override
				protected void onSelect( int index ) {
					engage( Dungeon.hero, index + 1 );
				}
			} );
		}
	}

	private void engage( Hero hero, int used ){
		if (used <= 0 || used > charge || hero.buff( Drive.class ) != null) return;
		charge -= used;
		updateQuickslot();

		Drive d = Buff.affect( hero, Drive.class );
		d.start( used * perCharge(), hot( used ) );
		hero.sprite.showStatus( 0xF0B870, Messages.get( this, hot( used ) ? "overdrive" : "drive" ) );
		hero.sprite.emitter().burst( Speck.factory( Speck.STEAM ), 10 );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 1.3f );
		GLog.p( Messages.get( this, "engaged", used * perCharge() ) );

		//쓴 칸만큼 경험이 쌓여 강화됨
		exp += used;
		while (level() < levelCap && exp >= 4 + level()){
			exp -= 4 + level();
			upgrade();
			GLog.p( Messages.get( this, "levelup" ) );
		}

		hero.spendAndNext( 1f );
	}

	@Override
	public String desc() {
		String desc = Messages.get( this, masterForged ? "master_desc" : "desc", perCharge() );
		if (isEquipped( Dungeon.hero )){
			desc += "\n\n" + (cursed ? Messages.get( this, "desc_cursed" ) : Messages.get( this, "desc_worn", cap() ));
		}
		if (masterForged) desc += "\n\n" + Messages.get( this, "master_note" );
		desc += Gacha.breakNote( this );
		return desc;
	}

	@Override
	protected ArtifactBuff passiveBuff() {
		return new windUp();
	}

	@Override
	public void charge( Hero target, float amount ) {
		if (charge < cap()){
			partialCharge += 0.25f * amount;
			while (partialCharge >= 1f){
				partialCharge--;
				charge++;
			}
			if (charge >= cap()){ charge = cap(); partialCharge = 0; }
			updateQuickslot();
		}
	}

	//태엽이 저절로 감김: 강화 0에서 칸당 45턴, 강화 10에서 30턴
	public class windUp extends ArtifactBuff {
		@Override
		public boolean act() {
			if (charge < cap() && !cursed && target.buff( MagicImmune.class ) == null
					&& target.buff( Drive.class ) == null && Regeneration.regenOn()){
				float gain = 1f / (45f - 1.5f * level()) * (masterForged ? 1.25f : 1f) * (1f + Gacha.BREAK_LUCK * (limitBreak - 1));
				gain *= rate( target );
				partialCharge += gain;
				while (partialCharge >= 1f){
					partialCharge--;
					charge++;
					if (charge >= cap()){ charge = cap(); partialCharge = 0; }
				}
				updateQuickslot();
			}
			spend( TICK );
			return true;
		}
	}

	private static final String EXP_KEY = "exo_exp";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( EXP_KEY, exp );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		updateCap();
		exp = bundle.getInt( EXP_KEY );
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}

	//가동 중: 시간 거품처럼 영웅의 행동이 시간을 쓰지 않음. 공격해도 풀리지 않음
	public static class Drive extends Swiftthistle.TimeBubble {

		private int total = 3;
		private boolean overheat = false;
		private boolean penaltyDone = false;

		public void start( int turns, boolean hot ){
			total = turns;
			overheat = hot;
			reset( turns );
		}

		@Override
		public int icon() {
			return BuffIndicator.TIME;
		}

		@Override
		public void tintIcon( Image icon ) {
			if (overheat) icon.hardlight( 1f, 0.45f, 0.2f );
			else icon.hardlight( 0.95f, 0.75f, 0.4f );
		}

		@Override
		public float iconFadePercent() {
			return Math.max( 0, (total - left) / (float) total );
		}

		@Override
		public String name() {
			return Messages.get( this, "name" );
		}

		@Override
		public String desc() {
			return Messages.get( this, overheat ? "desc_hot" : "desc", dispTurns( Math.max( 0, left ) ) );
		}

		@Override
		public void detach() {
			if (overheat && !penaltyDone && target != null && target.isAlive()){
				penaltyDone = true;
				Buff.affect( target, Vulnerable.class, total );
				int dmg = Math.max( 1, Math.round( target.HT * OVERHEAT_DMG_PER_TURN * total ) );
				Buff.affect( target, Viscosity.DeferedDamage.class ).extend( dmg );
				if (target.sprite != null){
					target.sprite.showStatus( CharSprite.NEGATIVE, Messages.get( this, "overheat" ) );
					target.sprite.emitter().burst( Speck.factory( Speck.STEAM ), 14 );
				}
				GLog.w( Messages.get( this, "overheat_log", total, dmg ) );
				Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, 0.8f );
			}
			super.detach();
		}

		private static final String TOTAL = "exo_total";
		private static final String HOT = "exo_hot";
		private static final String DONE = "exo_done";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( TOTAL, total );
			bundle.put( HOT, overheat );
			bundle.put( DONE, penaltyDone );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			total = bundle.contains( TOTAL ) ? bundle.getInt( TOTAL ) : 3;
			overheat = bundle.getBoolean( HOT );
			penaltyDone = bundle.getBoolean( DONE );
		}
	}
}
