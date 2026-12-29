/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.items.artifacts;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Regeneration;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Acidic;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Eye;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RipperDemon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Scorpio;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Succubus;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ElmoParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfEnergy;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

//모드 유물: 악마 계약서 (12-29, 사용자 요청) — 뒤집힌 던전에서만 메마른 장미 대신 던전에 나오는 유물 (Generator.artifactClass)
//서명하면 무작위 악마가 계약에 묶여 동료로 싸움. 능력치는 영웅 레벨에 비례하고, 25레벨에 원래 악마의 70%로 가장 셈
public class DemonContract extends Artifact {

	{
		image = ItemSpriteSheet.ARTIFACT_CONTRACT;

		levelCap = 10;

		charge = 100;
		chargeCap = 100;

		defaultAction = AC_SIGN;
	}

	public static final String AC_SIGN  = "SIGN";
	public static final String AC_CALL  = "CALL";
	public static final String AC_BREAK = "BREAK";

	public static final float MAX_POWER = 0.70f;
	private static final float FULL_LEVEL = 25f;

	private int demonID = 0;

	//뒤집힌 던전에서만 효력이 있음
	private static boolean valid(){
		return InvertedDungeon.on();
	}

	//계약에 묶여 나와 있는 악마 (없으면 null)
	public Mob demon(){
		if (demonID == 0) return null;
		Actor a = Actor.findById( demonID );
		if (a instanceof Mob && ((Mob) a).isAlive() && ((Mob) a).buff( Pact.class ) != null) return (Mob) a;
		return null;
	}

	@Override
	public int image(){
		return demonID != 0 && Dungeon.level != null && demon() != null ? gilt( ItemSpriteSheet.ARTIFACT_CONTRACT_LIT ) : super.image();
	}

	@Override
	public String defaultAction(){
		return demon() != null ? AC_CALL : AC_SIGN;
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		if (!valid() || !isEquipped( hero ) || cursed || hero.buff( MagicImmune.class ) != null) return actions;
		if (demon() != null){
			actions.add( AC_CALL );
			actions.add( AC_BREAK );
		} else if (charge >= chargeCap){
			actions.add( AC_SIGN );
		}
		return actions;
	}

	@Override
	public void execute( final Hero hero, String action ){
		super.execute( hero, action );

		if (hero.buff( MagicImmune.class ) != null) return;

		if (action.equals( AC_SIGN )){
			if (!valid())                    GLog.w( Messages.get( this, "void" ) );
			else if (demon() != null)        GLog.i( Messages.get( this, "bound" ) );
			else if (!isEquipped( hero ))    GLog.i( Messages.get( Artifact.class, "need_to_equip" ) );
			else if (cursed)                 GLog.i( Messages.get( this, "cursed" ) );
			else if (charge < chargeCap)     GLog.i( Messages.get( this, "no_charge" ) );
			else                             sign( hero );

		} else if (action.equals( AC_CALL )){
			call( hero );

		} else if (action.equals( AC_BREAK ) && demon() != null){
			GameScene.show( new WndOptions( new ItemSprite( this ), Messages.titleCase( name() ),
					Messages.get( this, "break_text", demon().name() ),
					Messages.get( this, "break_yes" ), Messages.get( this, "break_no" ) ){
				@Override
				protected void onSelect( int index ){
					if (index == 0) dismiss( hero );
				}
			} );
		}
	}

	//───────────────────────── 서명 ─────────────────────────

	//영웅 레벨에 따라 응하는 악마가 달라짐
	private static Class<? extends Mob> roll( int lvl ){
		ArrayList<Class<? extends Mob>> kinds = new ArrayList<>();
		kinds.add( RipperDemon.class );
		kinds.add( Succubus.class );
		if (lvl >= 15) kinds.add( Eye.class );
		if (lvl >= 19) kinds.add( Random.Int( 20 ) == 0 ? Acidic.class : Scorpio.class );
		return Random.element( kinds );
	}

	private void sign( Hero hero ){
		int cell = freeCell( hero );
		if (cell == -1){
			GLog.i( Messages.get( this, "no_space" ) );
			return;
		}

		Mob m = Reflection.newInstance( roll( hero.lvl ) );
		//이 층의 악마처럼 다시 약해지거나 강해지지 않게 함 (능력치는 계약이 정함)
		m.invertedScaled = true;
		m.invertedXp = true;
		m.EXP = 0;
		m.pos = cell;
		Pact p = new Pact();
		p.baseHT = m.HT;
		p.attachTo( m );
		p.settle( true );
		m.state = m.WANDERING;
		demonID = m.id();

		GameScene.add( m, 1f );
		Dungeon.level.occupyCell( m );
		CellEmitter.get( cell ).burst( ElmoParticle.FACTORY, 10 );
		CellEmitter.get( cell ).start( ShadowParticle.UP, 0.05f, 12 );
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 1f, 0.8f );
		GLog.p( Messages.get( this, "signed", m.name() ) );

		hero.spend( 1f );
		hero.busy();
		hero.sprite.operate( hero.pos );
		Invisibility.dispel( hero );
		Talent.onArtifactUsed( hero );
		CollectorBonus.onUse( hero, DemonContract.class );
		charge -= chargeCap;   //도금해서 더 모아 둔 잉크는 남음
		partialCharge = 0;
		learn( 10 );
		updateQuickslot();
	}

	// ───── 계약서의 폭주 (RelicRage) ─────

	@Override
	public void beforeRage( Hero hero ){
		Mob m = demon();
		if (m != null) vanish( m );
		demonID = 0;
	}

	//악마 하나가 잠시 뛰쳐나와 싸움
	public static void rampage( Hero hero, int turns ){
		int cell = freeCell( hero );
		if (cell == -1) return;
		Mob m = Reflection.newInstance( roll( Math.max( 19, hero.lvl ) ) );
		m.invertedScaled = true;
		m.invertedXp = true;
		m.EXP = 0;
		m.pos = cell;
		Pact p = new Pact();
		p.baseHT = m.HT;
		p.left = Math.max( 1, turns );
		p.attachTo( m );
		p.settle( true );
		m.state = m.WANDERING;
		GameScene.add( m, 1f );
		Dungeon.level.occupyCell( m );
		CellEmitter.get( cell ).burst( ElmoParticle.FACTORY, 10 );
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 0.8f, 0.8f );
	}

	private static boolean wild( Mob m ){
		Pact p = m.buff( Pact.class );
		return p != null && p.left >= 0;
	}

	public static int rampaging(){
		int n = 0;
		for (Mob m : Dungeon.level.mobs) if (m.isAlive() && wild( m )) n++;
		return n;
	}

	//폭주가 끝나면 돌려보냄
	public static void sendBack( Mob m ){
		if (m.isAlive() && wild( m )) vanish( m );
	}

	private static int freeCell( Hero hero ){
		ArrayList<Integer> cells = new ArrayList<>();
		for (int i : PathFinder.NEIGHBOURS8){
			int c = hero.pos + i;
			if (Actor.findChar( c ) == null && Dungeon.level.passable[c]) cells.add( c );
		}
		return cells.isEmpty() ? -1 : Random.element( cells );
	}

	//곁으로 불러옴
	private void call( Hero hero ){
		Mob m = demon();
		if (m == null) return;
		if (Dungeon.level.adjacent( m.pos, hero.pos )){
			GLog.i( Messages.get( this, "beside", m.name() ) );
			return;
		}
		int cell = freeCell( hero );
		if (cell == -1 || !Dungeon.level.mobs.contains( m )){
			GLog.i( Messages.get( this, "no_space" ) );
			return;
		}
		ScrollOfTeleportation.appear( m, cell );
		Dungeon.level.occupyCell( m );
		m.clearEnemy();
		CellEmitter.get( cell ).burst( ElmoParticle.FACTORY, 6 );
		hero.spend( 1f );
		hero.busy();
		hero.sprite.operate( hero.pos );
	}

	//계약을 끝냄. 남은 체력의 절반만큼 충전량이 돌아옴
	private void dismiss( Hero hero ){
		Mob m = demon();
		if (m == null) return;
		charge = Math.min( cap(), charge + Math.round( 50f * m.HP / m.HT ) );
		GLog.i( Messages.get( this, "broken", m.name() ) );
		vanish( m );
		demonID = 0;
		hero.spend( 1f );
		hero.busy();
		hero.sprite.operate( hero.pos );
		updateQuickslot();
	}

	private static void vanish( Mob m ){
		if (m.sprite != null && m.sprite.visible) CellEmitter.get( m.pos ).start( ShadowParticle.UP, 0.05f, 10 );
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 0.7f, 1.2f );
		m.HP = 0;
		m.destroy();
		if (m.sprite != null) m.sprite.killAndErase();
	}

	//유물수집가 '대신 치르는 값': 쓰러질 때 계약한 악마가 대신 사라지고, 악마에게 남은 체력의 절반으로 버팀
	public static boolean payFor( Hero hero ){
		if (!CollectorBonus.active( hero, DemonContract.class )) return false;
		DemonContract c = hero.belongings.getItem( DemonContract.class );
		Mob m = c == null ? null : c.demon();
		if (m == null || !Dungeon.level.mobs.contains( m )) return false;
		hero.HP = Math.max( 1, Math.min( hero.HT, Math.round( m.HP * Math.min( 1f, 0.5f * CollectorBonus.grace( c ) ) ) ) );
		hero.interrupt();
		if (hero.sprite != null) hero.sprite.emitter().start( ShadowParticle.UP, 0.05f, 12 );
		GLog.w( Messages.get( c, "paid", m.name() ) );
		vanish( m );
		c.demonID = 0;
		c.updateQuickslot();
		return true;
	}

	//───────────────────────── 충전과 성장 ─────────────────────────

	private void learn( int amount ){
		exp += amount;
		if (exp >= 20 * (level() + 1) && level() < levelCap){
			exp -= 20 * (level() + 1);
			upgrade();
			Catalog.countUse( DemonContract.class );
			GLog.p( Messages.get( this, "levelup" ) );
		}
	}

	//악마가 직접 쓰러뜨리면 더 많이 배움 (Mob.die)
	public static void onEnemyDeath( Mob dead, Object cause ){
		if (Dungeon.hero == null || dead.alignment != Char.Alignment.ENEMY || !InvertedDungeon.on()) return;
		DemonContract c = Dungeon.hero.belongings.getItem( DemonContract.class );
		if (c == null || !c.isEquipped( Dungeon.hero ) || c.cursed) return;
		Mob m = c.demon();
		if (m == null) return;
		if (cause == m) c.learn( 10 );
		else if (Dungeon.level.distance( m.pos, dead.pos ) <= 8) c.learn( 4 );
	}

	@Override
	public String desc(){
		if (!valid()) return Messages.get( this, "desc_void" );
		String desc = super.desc();
		if (Dungeon.hero != null && isEquipped( Dungeon.hero )){
			desc += "\n\n" + (cursed ? Messages.get( this, "desc_cursed" )
					: Messages.get( this, "desc_equipped", Math.round( 100 * power( Dungeon.hero.lvl ) ) ));
			Mob m = demon();
			if (m != null) desc += "\n\n" + Messages.get( this, "desc_bound", m.name(), m.HP, m.HT );
		}
		return desc;
	}

	@Override
	public String status(){
		Mob m = demon();
		return m != null ? (m.HP * 100 / m.HT) + "%" : super.status();
	}

	@Override
	protected ArtifactBuff passiveBuff(){
		return new Ink();
	}

	@Override
	public void charge( Hero target, float amount ){
		if (cursed || target.buff( MagicImmune.class ) != null || !valid()) return;
		Mob m = demon();
		if (m != null){
			m.HP = Math.min( m.HT, m.HP + Math.round( (1 + level() / 3f) * amount ) );
		} else if (charge < cap()){
			charge = Math.min( cap(), charge + Math.round( 4 * amount ) );
			if (charge == cap()) filled();
		}
		updateQuickslot();
	}

	private void filled(){
		partialCharge = 0;
		GLog.p( Messages.get( this, "charged" ) );
	}

	private static final String DEMON = "demon";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( DEMON, demonID );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		demonID = bundle.getInt( DEMON );
	}

	//악마가 없는 동안 서명란의 잉크가 다시 차오름
	public class Ink extends ArtifactBuff {
		@Override
		public boolean act(){
			spend( TICK );
			if (target.buff( MagicImmune.class ) != null || !valid()) return true;
			Mob m = demon();
			if (m == null){
				if (demonID != 0){
					demonID = 0;
					updateQuickslot();
				}
				if (cursed){
					//저주받으면 계약서가 피를 요구함
					if (Random.Int( 150 ) == 0 && target.HP > 3){
						target.damage( Math.max( 1, target.HT / 20 ), this );
						if (target.sprite != null) target.sprite.emitter().burst( ShadowParticle.CURSE, 6 );
					}
				} else if (charge < cap() && Regeneration.regenOn()){
					//100을 채우는 데 400턴(+0)에서 200턴(+10)
					partialCharge += rate( target ) / (4f - 0.2f * level());
					while (partialCharge >= 1 && charge < cap()){
						partialCharge--;
						charge++;
					}
					if (charge >= cap()) filled();
					updateQuickslot();
				}
			} else if (m.HP < m.HT && Regeneration.regenOn()){
				//계약자의 곁에서 천천히 아묾: 턴마다 최대 체력의 0.4%(+0)에서 1%(+10)
				partialCharge += m.HT * (0.004f + 0.0006f * level());
				if (partialCharge >= 1){
					int heal = (int) partialCharge;
					partialCharge -= heal;
					m.HP = Math.min( m.HT, m.HP + heal );
					updateQuickslot();
				}
			}
			return true;
		}
	}

	//───────────────────────── 계약에 묶인 악마 ─────────────────────────

	//영웅 레벨에 비례 (25레벨에 원래 악마의 70%). 이른 층에서도 주울 수 있어서 1레벨에도 조금은 쓸모가 있게 0이 아니라 15%에서 시작
	public static float power( int lvl ){
		return MAX_POWER * (0.15f + 0.85f * Math.min( 1f, lvl / FULL_LEVEL ));
	}

	public static class Pact extends AllyBuff {

		{
			type = buffType.POSITIVE;
		}

		private int baseHT = 1;
		private int lvl = 0;
		private int left = -1;   //계약서가 폭주해 뛰쳐나온 악마의 남은 턴 (-1은 서명한 악마)

		@Override
		public boolean attachTo( Char target ){
			if (!super.attachTo( target )) return false;
			if (target instanceof Mob){
				((Mob) target).tame();
				((Mob) target).EXP = 0;
			}
			return true;
		}

		//체력을 지금 레벨에 맞춤
		private void settle( boolean full ){
			lvl = Dungeon.hero == null ? 1 : Dungeon.hero.lvl;
			int was = target.HT;
			target.HT = Math.max( 5, Math.round( baseHT * power( lvl ) ) );
			target.HP = full ? target.HT : Math.min( target.HT, target.HP + Math.max( 0, target.HT - was ) );
		}

		@Override
		public boolean act(){
			if (left >= 0 && --left < 0){
				vanish( (Mob) target );
				return true;
			}
			if (Dungeon.hero != null && lvl != Dungeon.hero.lvl) settle( false );
			spend( TICK );
			return true;
		}

		//피해·방어는 체력과 같은 비율, 명중·회피는 조금 덜 깎음 (InvertedDungeon.factor)
		public float factor( int stat ){
			float p = power( Dungeon.hero == null ? 1 : Dungeon.hero.lvl );
			if (left < 0) p *= CollectorBonus.surge();   //유물 개방
			if (stat == InvertedDungeon.ACC || stat == InvertedDungeon.EVA) return (float) Math.sqrt( MAX_POWER * p );
			return p;
		}

		@Override
		public int icon(){
			return BuffIndicator.CORRUPT;
		}

		@Override
		public void tintIcon( Image icon ){
			icon.hardlight( 1f, 0.35f, 0.25f );
		}

		@Override
		public String desc(){
			return Messages.get( this, "desc", Math.round( 100 * power( lvl ) ) );
		}

		private static final String BASE = "base_ht", LVL = "lvl", LEFT = "left";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( BASE, baseHT );
			bundle.put( LVL, lvl );
			bundle.put( LEFT, left );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			baseHT = bundle.getInt( BASE );
			lvl = bundle.getInt( LVL );
			left = bundle.contains( LEFT ) ? bundle.getInt( LEFT ) : -1;
		}
	}
}
