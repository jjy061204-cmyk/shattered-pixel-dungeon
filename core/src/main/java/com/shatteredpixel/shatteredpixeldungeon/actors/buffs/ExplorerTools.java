/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 탐험가의 도구가방에서 꺼내 던지는 전용 소모품들과 그 효과
 *  - 실제 소모품은 없고, 도구가방의 충전을 쓸 때마다 이 중 하나가 무작위로 발동함
 *  - 아군(동료·테이머 자신)에게만 던짐
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.AntiMagic;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

public class ExplorerTools {

	public enum Tool {
		SALVE,      //응급 연고: 최대 체력 30% 즉시 회복
		TONIC,      //약초 진액: 10턴 동안 매 턴 최대 체력 3% 회복
		WHETSTONE,  //숫돌 가루: 다음 공격 2번의 피해 +50%
		SPRINT,     //질주 사탕: 10턴 동안 이동 속도 1.5배
		WARD,       //마력 차단 부적: 15턴 동안 받는 마법 피해 -40%
		TAPE,       //강철 테이프: 20턴 동안 최대 체력 25%만큼 보호막
		EYEDROP,    //집중 안약: 12턴 동안 명중 +30%, 회피 +20%
		CANDY;      //용기 사탕: 나쁜 상태를 모두 풀고 최대 체력 15% 회복

		public String title(){
			return Messages.get( ExplorerTools.class, "tool_" + name().toLowerCase( java.util.Locale.ENGLISH ) );
		}
	}

	//도구를 아군에게 씀 (pow: 도구가방의 위력, 처음 50%에서 테이머 레벨 6마다 10%씩 올라 30레벨에 100%)
	public static void apply( Char ch, Tool t ){
		apply( ch, t, 1f );
	}

	public static void apply( Char ch, Tool t, float pow ){
		if (ch == null || !ch.isAlive()) return;
		switch (t){
			case SALVE:
				heal( ch, Math.max( 1, Math.round( ch.HT * 0.3f * pow ) ) );
				break;
			case TONIC:
				Buff.affect( ch, Tonic.class ).set( 10, 0.03f * pow );
				break;
			case WHETSTONE:
				Buff.affect( ch, Whetstone.class ).set( 2, 0.5f * pow );
				break;
			case SPRINT:
				Buff.prolong( ch, Sprint.class, Sprint.DURATION ).pow = pow;
				break;
			case WARD:
				Buff.prolong( ch, Ward.class, Ward.DURATION ).pow = pow;
				break;
			case TAPE:
				Buff.affect( ch, Tape.class ).set( Math.max( 2, Math.round( ch.HT * 0.25f * pow ) ) );
				break;
			case EYEDROP:
				Buff.prolong( ch, Eyedrop.class, Eyedrop.DURATION ).pow = pow;
				break;
			case CANDY:
				for (Buff b : ch.buffs().toArray( new Buff[0] )){
					if (b.type == Buff.buffType.NEGATIVE && !(b instanceof AllyBuff) && !(b instanceof LostInventory)){
						b.detach();
					}
				}
				heal( ch, Math.max( 1, Math.round( ch.HT * 0.15f * pow ) ) );
				break;
		}
		if (ch.sprite != null && ch.sprite.parent != null){
			ch.sprite.showStatus( CharSprite.POSITIVE, t.title() );
			ch.sprite.emitter().burst( Speck.factory( Speck.STAR ), 5 );
		}
	}

	static void heal( Char ch, int amt ){
		int h = Math.min( amt, ch.HT - ch.HP );
		if (h <= 0) return;
		ch.HP += h;
		if (ch.sprite != null){
			ch.sprite.emitter().burst( Speck.factory( Speck.HEALING ), 3 );
			ch.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( h ), FloatingText.HEALING );
		}
	}

	// ── 다른 코드에서 부르는 효과

	//숫돌 가루: 맞힌 공격의 피해 배율 (한 번 쓸 때마다 남은 횟수가 줄어듦)
	public static float edgeFactor( Char attacker ){
		Whetstone w = attacker == null ? null : attacker.buff( Whetstone.class );
		if (w == null) return 1f;
		float f = 1f + w.bonus;
		w.use();
		return f;
	}

	public static float speedFactor( Char ch ){
		Sprint s = ch.buff( Sprint.class );
		return s != null ? 1f + 0.5f * s.pow : 1f;
	}

	//도구가방 설명에 쓰는 도구 한 줄 (지금 위력 반영)
	public static String toolDesc( Tool t, float pow ){
		String k = "tool_" + t.name().toLowerCase( java.util.Locale.ENGLISH ) + "_desc";
		switch (t){
			case SALVE: return Messages.get( ExplorerTools.class, k, Math.round( 30 * pow ) );
			case TONIC: return Messages.get( ExplorerTools.class, k, String.format( java.util.Locale.ROOT, "%.1f", 3 * pow ) );
			case WHETSTONE: return Messages.get( ExplorerTools.class, k, Math.round( 50 * pow ) );
			case SPRINT: return Messages.get( ExplorerTools.class, k, String.format( java.util.Locale.ROOT, "%.2f", 1 + 0.5f * pow ) );
			case WARD: return Messages.get( ExplorerTools.class, k, Math.round( 40 * pow ) );
			case TAPE: return Messages.get( ExplorerTools.class, k, Math.round( 25 * pow ) );
			case EYEDROP: return Messages.get( ExplorerTools.class, k, Math.round( 30 * pow ), Math.round( 20 * pow ) );
			default: return Messages.get( ExplorerTools.class, k, Math.round( 15 * pow ) );
		}
	}

	//마력 차단 부적: 마법 피해(완드·마법 탄·빔 등)를 40% 덜 받음
	public static int ward( Char ch, int dmg, Object src ){
		Ward w = ch.buff( Ward.class );
		if (dmg <= 0 || src == null || w == null) return dmg;
		Class<?> c = src instanceof Class ? (Class<?>) src : src.getClass();
		for (Class<?> r : AntiMagic.RESISTS){
			if (r.isAssignableFrom( c )) return Math.round( dmg * (1f - 0.4f * w.pow) );
		}
		return dmg;
	}

	public static float accFactor( Char ch ){
		Eyedrop e = ch == null ? null : ch.buff( Eyedrop.class );
		return e != null ? 1f + 0.3f * e.pow : 1f;
	}

	public static float evaFactor( Char ch ){
		Eyedrop e = ch == null ? null : ch.buff( Eyedrop.class );
		return e != null ? 1f + 0.2f * e.pow : 1f;
	}

	// ───────────────────────── 버프 ─────────────────────────

	//약초 진액: 매 턴 최대 체력의 3%
	public static class Tonic extends Buff {
		{ type = buffType.POSITIVE; }

		int left;
		float pct = 0.03f;

		public void set( int turns, float pct ){
			left = Math.max( left, turns );
			this.pct = Math.max( this.pct == 0.03f && left == turns ? 0 : this.pct, pct );
		}

		@Override
		public boolean act(){
			if (target.HP < target.HT){
				heal( target, Math.max( 1, Math.round( target.HT * pct ) ) );
			}
			if (--left <= 0) detach();
			spend( TICK );
			return true;
		}

		@Override public int icon(){ return BuffIndicator.HERB_HEALING; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0x9CFF7A ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (10f - left) / 10f ); }
		@Override public String iconTextDisplay(){ return Integer.toString( left ); }
		@Override public String name(){ return Messages.get( ExplorerTools.class, "tonic_name" ); }
		@Override public String desc(){ return Messages.get( ExplorerTools.class, "tonic_desc", String.format( java.util.Locale.ROOT, "%.1f", pct * 100 ), left ); }

		@Override
		public void storeInBundle( Bundle bundle ){ super.storeInBundle( bundle ); bundle.put( "left", left ); bundle.put( "pct", pct ); }
		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle ); left = bundle.getInt( "left" ); pct = bundle.contains( "pct" ) ? bundle.getFloat( "pct" ) : 0.03f;
		}
	}

	//숫돌 가루: 다음 공격 2번의 피해 +50% (20턴 안에 쓰지 않으면 사라짐)
	public static class Whetstone extends Buff {
		{ type = buffType.POSITIVE; }

		int hits, time;
		float bonus = 0.5f;

		public void set( int n, float bonus ){
			hits = Math.max( hits, n );
			this.bonus = bonus;
			time = 20;
		}

		void use(){
			if (--hits <= 0) detach();
		}

		@Override
		public boolean act(){
			if (--time <= 0) detach();
			spend( TICK );
			return true;
		}

		@Override public int icon(){ return BuffIndicator.WEAPON; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0xFFB060 ); }
		@Override public String iconTextDisplay(){ return Integer.toString( hits ); }
		@Override public String name(){ return Messages.get( ExplorerTools.class, "whetstone_name" ); }
		@Override public String desc(){ return Messages.get( ExplorerTools.class, "whetstone_desc", hits, Math.round( bonus * 100 ), time ); }

		@Override
		public void storeInBundle( Bundle bundle ){ super.storeInBundle( bundle ); bundle.put( "hits", hits ); bundle.put( "time", time ); bundle.put( "bonus", bonus ); }
		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle ); hits = bundle.getInt( "hits" ); time = bundle.getInt( "time" );
			bonus = bundle.contains( "bonus" ) ? bundle.getFloat( "bonus" ) : 0.5f;
		}
	}

	//질주 사탕: 이동 속도 1.5배
	public static class Sprint extends FlavourBuff {
		public static final float DURATION = 10f;
		{ type = buffType.POSITIVE; announced = false; }
		@Override public int icon(){ return BuffIndicator.HASTE; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0x7AF0FF ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (DURATION - visualcooldown()) / DURATION ); }
		@Override public String name(){ return Messages.get( ExplorerTools.class, "sprint_name" ); }
		@Override public String desc(){ return Messages.get( ExplorerTools.class, "sprint_desc", String.format( java.util.Locale.ROOT, "%.2f", 1 + 0.5f * pow ), dispTurns() ); }
		public float pow = 1f;
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "pow", pow ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); pow = b.contains( "pow" ) ? b.getFloat( "pow" ) : 1f; }
	}

	//마력 차단 부적: 받는 마법 피해 -40%
	public static class Ward extends FlavourBuff {
		public static final float DURATION = 15f;
		{ type = buffType.POSITIVE; announced = false; }
		@Override public int icon(){ return BuffIndicator.LIGHT_SHIELD; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0xC8A0FF ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (DURATION - visualcooldown()) / DURATION ); }
		@Override public String name(){ return Messages.get( ExplorerTools.class, "ward_name" ); }
		@Override public String desc(){ return Messages.get( ExplorerTools.class, "ward_desc", Math.round( 40 * pow ), dispTurns() ); }
		public float pow = 1f;
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "pow", pow ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); pow = b.contains( "pow" ) ? b.getFloat( "pow" ) : 1f; }
	}

	//집중 안약: 명중 +30%, 회피 +20%
	public static class Eyedrop extends FlavourBuff {
		public static final float DURATION = 12f;
		{ type = buffType.POSITIVE; announced = false; }
		@Override public int icon(){ return BuffIndicator.TARGETED; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0x8AFFC8 ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (DURATION - visualcooldown()) / DURATION ); }
		@Override public String name(){ return Messages.get( ExplorerTools.class, "eyedrop_name" ); }
		@Override public String desc(){ return Messages.get( ExplorerTools.class, "eyedrop_desc", Math.round( 30 * pow ), Math.round( 20 * pow ), dispTurns() ); }
		public float pow = 1f;
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "pow", pow ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); pow = b.contains( "pow" ) ? b.getFloat( "pow" ) : 1f; }
	}

	//강철 테이프: 20턴 동안 유지되는 보호막 (줄어들지 않다가 시간이 다 되면 사라짐)
	public static class Tape extends ShieldBuff {
		{ type = buffType.POSITIVE; }

		int left;

		public void set( int shield ){
			setShield( Math.max( shielding(), shield ) );
			left = 20;
		}

		@Override
		public boolean act(){
			if (--left <= 0 || shielding() <= 0){
				detach();
			}
			spend( TICK );
			return true;
		}

		@Override
		public void fx( boolean on ){
			if (target == null || target.sprite == null) return;
			if (on) target.sprite.add( CharSprite.State.SHIELDED );
			else if (target.buff( Barrier.class ) == null) target.sprite.remove( CharSprite.State.SHIELDED );
		}

		@Override public int icon(){ return BuffIndicator.ARMOR; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0xB0C8E0 ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (20f - left) / 20f ); }
		@Override public String iconTextDisplay(){ return Integer.toString( shielding() ); }
		@Override public String name(){ return Messages.get( ExplorerTools.class, "tape_name" ); }
		@Override public String desc(){ return Messages.get( ExplorerTools.class, "tape_desc", shielding(), left ); }

		@Override
		public void storeInBundle( Bundle bundle ){ super.storeInBundle( bundle ); bundle.put( "left", left ); }
		@Override
		public void restoreFromBundle( Bundle bundle ){ super.restoreFromBundle( bundle ); left = bundle.getInt( "left" ); }
	}

	//무작위 도구 (덤으로 하나 더 특성은 앞의 것과 다른 도구)
	public static Tool random( Tool except ){
		Tool t;
		do { t = Random.element( Tool.values() ); } while (t == except);
		return t;
	}
}
