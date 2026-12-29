package com.shatteredpixel.shatteredpixeldungeon.items.artifacts;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Light;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Regeneration;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RelicRage;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Elemental;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RuneSentinel;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Shaman;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Warlock;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFist;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfEnergy;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

//모드 유물: 인도자의 랜턴 (12-26, 사용자 요청)
//밝혀 두면 충전량을 계속 태우며 발광(1마다 30턴). 그동안 인접한 적이 때리면 확률로 피해 -10%와 실명을 함께 적용하고,
//투사체로 날아오는 마법(놀 주술사의 마탄·드워프 흑마법사의 마법·정령의 원거리 공격 등)은 모두 막음
public class GuidingLantern extends Artifact {

	{
		image = ItemSpriteSheet.ARTIFACT_LANTERN;

		levelCap = 10;

		charge = 3;
		chargeCap = 3;

		defaultAction = AC_LIGHT;
	}

	public static final String AC_LIGHT = "LIGHT";
	public static final String AC_SNUFF = "SNUFF";

	public static final int TURNS = 30;   //충전량 1로 빛나는 턴

	private int oil = 0;                  //끌 때 남아 있던 빛 (다음에 밝힐 때 이어서 씀)

	//지금 이 랜턴이 빛나고 있는지
	private boolean lit(){
		if (Dungeon.hero == null || !isEquipped( Dungeon.hero )) return false;
		Glow g = Dungeon.hero.buff( Glow.class );
		return g != null && !g.borrowed;
	}

	@Override
	public int image(){
		return lit() ? gilt( ItemSpriteSheet.ARTIFACT_LANTERN_LIT ) : super.image();
	}

	@Override
	public String defaultAction(){
		return lit() ? AC_SNUFF : AC_LIGHT;
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		if (isEquipped( hero ) && !cursed && hero.buff( MagicImmune.class ) == null){
			if (lit()) actions.add( AC_SNUFF );
			else if (charge > 0 || oil > 0) actions.add( AC_LIGHT );
		}
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );

		if (hero.buff( MagicImmune.class ) != null) return;

		if (action.equals( AC_LIGHT )){
			if (!isEquipped( hero ))              GLog.i( Messages.get( Artifact.class, "need_to_equip" ) );
			else if (cursed)                      GLog.i( Messages.get( this, "cursed" ) );
			else if (charge <= 0 && oil <= 0)     GLog.i( Messages.get( this, "no_charge" ) );
			else if (!lit())                      light( hero );

		} else if (action.equals( AC_SNUFF ) && lit()){
			hero.buff( Glow.class ).snuff();
			hero.sprite.operate( hero.pos );
		}
	}

	private void light( Hero hero ){
		boolean fresh = oil <= 0;
		if (fresh) burn();
		Glow glow = Buff.affect( hero, Glow.class );
		glow.borrowed = false;
		glow.left = fresh ? TURNS : oil;
		oil = 0;

		hero.spend( 1f );
		hero.busy();
		hero.sprite.operate( hero.pos );
		Sample.INSTANCE.play( Assets.Sounds.BURNING );
		hero.sprite.centerEmitter().burst( MagicMissile.WhiteParticle.YELLOW, 10 );
		//껐다 켜기만 되풀이하는 것은 유물을 쓴 것으로 치지 않음
		if (fresh){
			Talent.onArtifactUsed( hero );
			CollectorBonus.onUse( hero, GuidingLantern.class );
			CollectorBonus.guide( hero );
		}
		updateQuickslot();
	}

	//충전량 1을 태움
	private boolean burn(){
		if (charge <= 0) return false;
		charge--;
		learn( 10 );
		updateQuickslot();
		return true;
	}

	private void learn( int amount ){
		exp += amount;
		if (exp >= 40 * (level() + 1) && level() < levelCap){
			exp -= 40 * (level() + 1);
			upgrade();
			Catalog.countUse( GuidingLantern.class );
			GLog.p( Messages.get( this, "levelup" ) );
		}
	}

	@Override
	public Item upgrade(){
		super.upgrade();
		chargeCap = 3 + level() / 2;
		return this;
	}

	public static int blindChance( int level ){
		return 30 + 3 * level;
	}

	public static int blindTurns( int level ){
		return 3 + level / 5;
	}

	@Override
	public String desc(){
		String desc = super.desc();
		if (Dungeon.hero != null && isEquipped( Dungeon.hero )){
			desc += "\n\n" + (cursed ? Messages.get( this, "desc_cursed" )
					: Messages.get( this, "desc_equipped", TURNS, blindChance( level() ), blindTurns( level() ) ));
		}
		return desc;
	}

	@Override
	public boolean doUnequip( Hero hero, boolean collect, boolean single ){
		boolean on = lit();
		if (super.doUnequip( hero, collect, single )){
			if (on){
				Glow g = hero.buff( Glow.class );
				oil = g.left;
				g.detach();
			}
			return true;
		}
		return false;
	}

	@Override
	protected ArtifactBuff passiveBuff(){
		return new Kindling();
	}

	@Override
	public void charge( Hero target, float amount ){
		if (cursed || target.buff( MagicImmune.class ) != null || charge >= cap()) return;
		partialCharge += 0.2f * amount;
		settle();
	}

	private void settle(){
		while (partialCharge >= 1f && charge < cap()){
			partialCharge--;
			charge++;
		}
		if (charge >= cap()) partialCharge = 0;
		updateQuickslot();
	}

	private static final String OIL = "oil";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( OIL, oil );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		oil = bundle.getInt( OIL );
	}

	//꺼져 있는 동안 불씨가 되살아남
	public class Kindling extends ArtifactBuff {
		@Override
		public boolean act(){
			spend( TICK );
			if (target.buff( MagicImmune.class ) != null) return true;
			if (cursed){
				if (Random.Int( 100 ) == 0){
					Buff.prolong( target, Blindness.class, 5f );
					if (target.sprite != null && target.sprite.visible) target.sprite.centerEmitter().burst( MagicMissile.WhiteParticle.YELLOW, 12 );
				}
			} else if (charge < cap() && !lit() && Regeneration.regenOn()){
				partialCharge += rate( target ) / (60f - 2f * level());
				settle();
			}
			return true;
		}
	}

	// ───────────────────────── 발광 ─────────────────────────

	private static Glow glowOf( Char ch ){
		return ch == null || ch.buff( MagicImmune.class ) != null ? null : ch.buff( Glow.class );
	}

	//날아오는 마법을 쏘는 적 (번개와 빛줄기는 투사체가 아니므로 못 막음)
	private static boolean castsBolts( Char ch ){
		return ch instanceof Shaman || ch instanceof Warlock || ch instanceof Elemental || ch instanceof RuneSentinel
				|| ch instanceof YogFist.SoiledFist || ch instanceof YogFist.DarkFist;
	}

	//그 적이 멀리서 쏘는 마법이 빛에 막힐지 (유물수집가의 '한 수 앞'도 물어봄)
	public static boolean wards( Char attacker, Char defender ){
		return (glowOf( defender ) != null || RelicRage.on( defender, RelicRage.Kind.LANTERN )) && castsBolts( attacker );
	}

	//날아온 마법을 막음 (Char.hit). 바로 뒤에 defenseVerb가 불려 글자를 띄움
	public static boolean block( Char attacker, Char defender ){
		if (!wards( attacker, defender )) return false;
		Glow g = defender.buff( Glow.class );
		if (g != null){
			g.blocked = true;
			g.learn( 5 );
		}
		if (defender.sprite != null && defender.sprite.visible){
			defender.sprite.centerEmitter().burst( MagicMissile.WhiteParticle.YELLOW, 12 );
			Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 0.8f, 1.4f );
		}
		return true;
	}

	//방금 막았으면 그 글자 (Hero.defenseVerb)
	public static String blockVerb( Char ch ){
		Glow g = ch.buff( Glow.class );
		if (g == null || !g.blocked) return null;
		g.blocked = false;
		return Messages.get( GuidingLantern.class, "blocked" );
	}

	//인접한 적에게 맞음 (Hero.defenseProc)
	public static int onStruck( Hero hero, Char enemy, int damage ){
		Glow g = glowOf( hero );
		if (g == null || enemy == null || enemy.alignment == hero.alignment || !Dungeon.level.adjacent( enemy.pos, hero.pos )) return damage;
		int level = g.level();
		if (Random.Int( 100 ) >= blindChance( level ) * CollectorBonus.surge()) return damage;
		Buff.prolong( enemy, Blindness.class, blindTurns( level ) * CollectorBonus.surge() );
		if (enemy.sprite != null && enemy.sprite.visible) enemy.sprite.centerEmitter().burst( MagicMissile.WhiteParticle.YELLOW, 6 );
		g.learn( 5 );
		return damage <= 0 ? damage : damage - Math.max( 1, Math.round( damage * 0.1f ) );
	}

	public static class Glow extends Buff {

		{
			type = buffType.POSITIVE;
			announced = true;
		}

		private int left = TURNS;
		private int power = 0;              //빌린 빛의 강화 수치
		private boolean borrowed = false;   //성직자의 삼위일체로 낸 빛 (충전량을 쓰지 않고 30턴 뒤 꺼짐)
		private boolean blocked = false;

		private GuidingLantern lantern(){
			if (borrowed || !(target instanceof Hero)) return null;
			GuidingLantern l = ((Hero) target).belongings.getItem( GuidingLantern.class );
			return l != null && l.isEquipped( (Hero) target ) && !l.cursed ? l : null;
		}

		public void borrow( int level ){
			if (lantern() != null) return;
			borrowed = true;
			power = level;
			left = TURNS;
		}

		private int level(){
			GuidingLantern l = lantern();
			return l == null ? power : l.level();
		}

		private void learn( int amount ){
			GuidingLantern l = lantern();
			if (l != null) l.learn( amount );
		}

		@Override
		public boolean attachTo( Char target ){
			if (super.attachTo( target )){
				if (Dungeon.level != null){
					target.viewDistance = Math.max( Dungeon.level.viewDistance, Light.DISTANCE );
					Dungeon.observe();
				}
				return true;
			}
			return false;
		}

		@Override
		public void detach(){
			super.detach();
			if (!Light.lit( target )) target.viewDistance = Dungeon.level.viewDistance;
			Dungeon.observe();
			updateQuickslot();
		}

		//남은 빛을 랜턴에 남겨 두고 끔
		public void snuff(){
			GuidingLantern l = lantern();
			if (l != null) l.oil = left;
			detach();
		}

		//어둠에 빛이 깎임 (Light.weaken과 같은 자리)
		public void weaken( int turns ){
			left -= turns;
		}

		@Override
		public boolean act(){
			spend( TICK );
			if (target.buff( MagicImmune.class ) != null){
				snuff();
				return true;
			}
			left--;
			boolean fresh = false;
			while (left <= 0){
				GuidingLantern l = lantern();
				if (l == null || !l.burn()){
					GLog.w( Messages.get( this, "no_charge" ) );
					((Hero) target).interrupt();
					detach();
					return true;
				}
				left += TURNS;
				fresh = true;
			}
			if (fresh) CollectorBonus.guide( (Hero) target );
			return true;
		}

		@Override
		public int icon(){
			return BuffIndicator.LIGHT;
		}

		@Override
		public void tintIcon( Image icon ){
			icon.hardlight( 1f, 0.8f, 0.3f );
		}

		@Override
		public float iconFadePercent(){
			return Math.max( 0, (TURNS - left) / (float) TURNS );
		}

		@Override
		public String iconTextDisplay(){
			return Integer.toString( left );
		}

		@Override
		public String desc(){
			return Messages.get( this, "desc", blindChance( level() ), blindTurns( level() ), left );
		}

		@Override
		public void fx( boolean on ){
			if (on) target.sprite.add( CharSprite.State.ILLUMINATED );
			else if (target.buff( Light.class ) == null) target.sprite.remove( CharSprite.State.ILLUMINATED );
		}

		private static final String LEFT = "left", POWER = "power", BORROWED = "borrowed";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( LEFT, left );
			bundle.put( POWER, power );
			bundle.put( BORROWED, borrowed );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			left = bundle.getInt( LEFT );
			power = bundle.getInt( POWER );
			borrowed = bundle.getBoolean( BORROWED );
		}
	}
}
